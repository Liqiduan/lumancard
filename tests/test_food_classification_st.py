"""System Test for Food Classification Workflow.

This test demonstrates the full Lumancard workflow for organizing knowledge
about food classification, including:
- Creating hierarchical cards (parent, branch, sequence)
- Appending content and links
- Using [id] references in card bodies
- Verifying sequence compression with inherited titles
"""

import os
import pytest
from click.testing import CliRunner

from lumancard.cli import main


class TestFoodClassificationWorkflow:
    """System test for food classification knowledge organization."""

    def test_full_food_classification_workflow(self):
        """Complete food classification workflow test.
        
        This test runs through all phases of the Lumancard workflow:
        1. Creating card structure with hierarchy
        2. Appending content with references
        3. Verifying hierarchy and compression
        4. Verifying card content
        """
        runner = CliRunner()
        
        # All commands must run in the same isolated filesystem
        with runner.isolated_filesystem() as fs:
            # === Initialize ===
            result = runner.invoke(main, ['init'])
            assert result.exit_code == 0, f"Failed to init: {result.output}"
            
            # === Phase 1: Create Basic Structure ===
            self._create_basic_structure(runner)
            
            # === Phase 2: Append Content and Links ===
            self._append_content_and_links(runner)
            
            # === Phase 3: Verify Hierarchy ===
            self._verify_hierarchy(runner)
            
            # === Phase 4: Verify Content ===
            self._verify_content(runner)

    def _create_basic_structure(self, runner):
        """Create the basic card structure with hierarchy."""
        # Create root card 1
        result = runner.invoke(main, [
            'new', '1', '食物分类研究',
            '-b', '探索食物的多种分类维度及其营养价值'
        ])
        assert result.exit_code == 0, f"Failed to create card 1: {result.output}"
        
        # Create sequence cards (same topic continuation)
        result = runner.invoke(main, [
            'new', '1a', '植物性食物',
            '-b', '包括蔬菜、水果、谷物、豆类等'
        ])
        assert result.exit_code == 0, f"Failed to create card 1a: {result.output}"
        
        result = runner.invoke(main, [
            'new', '1b', '动物性食物',
            '-b', '包括肉类、蛋类、奶制品等'
        ])
        assert result.exit_code == 0, f"Failed to create card 1b: {result.output}"
        
        # Create 1c with no title
        result = runner.invoke(main, ['new', '1c'])
        assert result.exit_code == 0, f"Failed to create card 1c: {result.output}"
        
        # Create branch 1.1 (different classification dimension)
        result = runner.invoke(main, [
            'new', '1.1', '按营养成分分类',
            '-b', '从营养学角度分析食物价值'
        ])
        assert result.exit_code == 0, f"Failed to create card 1.1: {result.output}"
        
        # Create sub-sequences under 1.1
        result = runner.invoke(main, [
            'new', '1.1a', '高蛋白质食物',
            '-b', '[1a]: 豆类坚果; [1b]: 肉类鱼类'
        ])
        assert result.exit_code == 0, f"Failed to create card 1.1a: {result.output}"
        
        result = runner.invoke(main, [
            'new', '1.1b', '高维生素食物',
            '-b', '[1a]: 水果蔬菜'
        ])
        assert result.exit_code == 0, f"Failed to create card 1.1b: {result.output}"
        
        # Create 1.1c and 1.1d with no title
        result = runner.invoke(main, ['new', '1.1c'])
        assert result.exit_code == 0, f"Failed to create card 1.1c: {result.output}"
        
        result = runner.invoke(main, ['new', '1.1d'])
        assert result.exit_code == 0, f"Failed to create card 1.1d: {result.output}"
        
        # Create another branch 1.2
        result = runner.invoke(main, [
            'new', '1.2', '按烹饪方式分类',
            '-b', '生、煮、蒸、炒、烤等方式对营养的影响'
        ])
        assert result.exit_code == 0, f"Failed to create card 1.2: {result.output}"

    def _append_content_and_links(self, runner):
        """Append content with [id] references and links."""
        # Append to 1a with reference to 1.1a in body
        result = runner.invoke(main, [
            'append', '1a',
            '-b', '研究表明，植物性蛋白质如[1.1a]中的豆类，不仅富含蛋白，还含有大量膳食纤维。'
        ])
        assert result.exit_code == 0, f"Failed to append to 1a: {result.output}"
        
        # Append link to 1b
        result = runner.invoke(main, [
            'append', '1b',
            '-l', '[1.1a]: 动物蛋白与植物蛋白的对比研究'
        ])
        assert result.exit_code == 0, f"Failed to append to 1b: {result.output}"
        
        # Append to 1c (inherits title from 1b)
        result = runner.invoke(main, [
            'append', '1c',
            '-b', '尽管[1b]中的动物性食物蛋白质更全面，但过量摄入红肉与心血管疾病风险相关。'
        ])
        assert result.exit_code == 0, f"Failed to append to 1c: {result.output}"
        
        # Append to 1.1b with reference to 1a
        result = runner.invoke(main, [
            'append', '1.1b',
            '-b', '深绿色蔬菜如[1a]中的菠菜、西兰花，是维生素K和叶酸的极佳来源。'
        ])
        assert result.exit_code == 0, f"Failed to append to 1.1b: {result.output}"
        
        # Append to 1.1c (inherits title from 1.1b)
        result = runner.invoke(main, [
            'append', '1.1c',
            '-b', '脂溶性维生素（A、D、E、K）需要与[1b]中的脂肪一起摄入才能更好吸收。'
        ])
        assert result.exit_code == 0, f"Failed to append to 1.1c: {result.output}"
        
        # Append to 1.2 with links
        result = runner.invoke(main, [
            'append', '1.2',
            '-l', '[1a]: 生食最大程度保留维生素'
        ])
        assert result.exit_code == 0, f"Failed to append to 1.2: {result.output}"
        
        result = runner.invoke(main, [
            'append', '1.2',
            '-l', '[1.1b]: 过度烹饪破坏维生素'
        ])
        assert result.exit_code == 0, f"Failed to append to 1.2 (second link): {result.output}"

    def _verify_hierarchy(self, runner):
        """Verify the hierarchical structure with compressed sequences."""
        # Test root level listing - should only show root cards (no parent)
        result = runner.invoke(main, ['ls'])
        assert result.exit_code == 0, f"ls failed: {result.output}"
        output = result.output
        
        # Root level only shows cards without parents (0 and 1)
        assert '0: Global Index' in output
        assert '1: 食物分类研究' in output
        # Sequences (1a, 1b, 1c) and branches (1.1, 1.2) are children of 1, not shown at root
        
        # Test listing card 1 - should show its children
        result = runner.invoke(main, ['ls', '1'])
        assert result.exit_code == 0, f"ls 1 failed: {result.output}"
        output = result.output
        
        # Verify card 1 shows its children with compressed sequences
        # Note: 1a has title "植物性食物", 1b has title "动物性食物" (different)
        # 1c inherits title from 1b (same as 1b)
        # So 1a is separate, 1b-c are compressed
        assert '1: 食物分类研究' in output
        assert '1a: 植物性食物' in output  # 1a has different title, separate
        assert '1b-c: 动物性食物' in output  # 1b and 1c share inherited title, compressed
        assert '1.1: 按营养成分分类' in output
        assert '1.2: 按烹饪方式分类' in output
        
        # Test listing card 1.1
        result = runner.invoke(main, ['ls', '1.1'])
        assert result.exit_code == 0, f"ls 1.1 failed: {result.output}"
        output = result.output
        
        # Verify 1.1 shows 1.1a and compressed 1.1b-d
        assert '1.1: 按营养成分分类' in output
        assert '1.1a: 高蛋白质食物' in output  # Different title, separate
        assert '1.1b-d: 高维生素食物' in output  # Compressed with inherited title

    def _verify_content(self, runner):
        """Verify card content with [id] references."""
        # Verify 1a contains reference to 1.1a in body
        result = runner.invoke(main, ['get', '1a'])
        assert result.exit_code == 0, f"get 1a failed: {result.output}"
        output = result.output
        
        assert '# 1a 植物性食物' in output
        assert '包括蔬菜、水果、谷物、豆类等' in output
        assert '如[1.1a]中的豆类' in output  # Reference in body
        
        # Verify 1.1b contains reference to 1a in body
        result = runner.invoke(main, ['get', '1.1b'])
        assert result.exit_code == 0, f"get 1.1b failed: {result.output}"
        output = result.output
        
        assert '# 1.1b 高维生素食物' in output
        assert '深绿色蔬菜如[1a]中的菠菜' in output  # Reference in body
        
        # Verify 1c inherits title from 1b and contains reference to 1b
        result = runner.invoke(main, ['get', '1c'])
        assert result.exit_code == 0, f"get 1c failed: {result.output}"
        output = result.output
        
        assert '# 1c ' in output  # Empty title in file, but inherits in display
        assert '尽管[1b]中的动物性食物' in output  # Reference in body
        
        # Verify 1.2 has links
        result = runner.invoke(main, ['get', '1.2'])
        assert result.exit_code == 0, f"get 1.2 failed: {result.output}"
        output = result.output
        
        assert '[1a]: 生食最大程度保留维生素' in output
        assert '[1.1b]: 过度烹饪破坏维生素' in output
